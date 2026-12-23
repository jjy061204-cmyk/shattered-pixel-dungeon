/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 계약의 인장: 어나더 테이머 '소환사'의 전용 유물 (12-24, 사용자 요청 — 두 번째 전직 '계약의 소환사' 대신)
 *  - 다른 효과는 없음. 유물 칸에 장착해야 쓸 수 있음 (12-24 밤, 사용자 요청 — 전에는 칸을 쓰지 않는 가방 도구였음). 지시에는 턴이 들지 않음
 *  - 말린 장미처럼 칸을 골라 나와 있는 소환수 모두에게 지시: 적 = 집중 공격 / 빈 자리 = 가서 지킴 / 소환사 = 곁으로 돌아옴
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public class ContractSeal extends Artifact {

	public static final String AC_DIRECT = "DIRECT";

	{
		image = ItemSpriteSheet.CONTRACT_SEAL;
		unique = true;
		bones = false;
		levelKnown = true;
		cursedKnown = true;
		defaultAction = AC_DIRECT;
	}

	//예전 저장의 인장(가방 도구)을 한 번만 유물 칸으로 옮기려고 적어 둠
	private boolean slotted = false;
	private static final String SLOTTED = "slotted";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( SLOTTED, slotted );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		slotted = bundle.getBoolean( SLOTTED );
	}

	//끼고 벗을 수 있지만 버리거나 던질 수는 없음 (전용 유물)
	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		if (isEquipped( hero )) actions.add( AC_DIRECT );
		return actions;
	}

	@Override
	protected ArtifactBuff passiveBuff(){
		return new Mark();
	}
	//장착 중 표시. 효과는 없음
	public class Mark extends ArtifactBuff {}

	@Override
	public boolean isIdentified(){
		return true;
	}

	@Override
	public int visiblyUpgraded(){
		return 0;
	}

	@Override
	public int value(){
		return 0;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_DIRECT )){
			if (!isEquipped( hero )){
				GLog.i( Messages.get( Artifact.class, "need_to_equip" ) );
				return;
			}
			if (TamerPartner.activePartners().isEmpty()){
				GLog.w( Messages.get( this, "none_out" ) );
				return;
			}
			GameScene.selectCell( director );
		}
	}

	private static final CellSelector.Listener director = new CellSelector.Listener(){
		@Override
		public void onSelect( Integer cell ){
			if (cell != null) direct( cell );
		}
		@Override
		public String prompt(){
			return Messages.get( ContractSeal.class, "prompt" );
		}
	};

	private static void direct( int cell ){
		ArrayList<Mob> out = TamerPartner.activePartners();
		if (out.isEmpty()) return;
		Char ch = Dungeon.level.heroFOV[cell] ? Actor.findChar( cell ) : null;

		if (ch == Dungeon.hero){
			for (Mob m : out) TamerPartner.bond( m ).followOrder();
			GLog.i( Messages.get( ContractSeal.class, "said_follow" ) );

		} else if (ch != null && ch.alignment == Char.Alignment.ENEMY){
			for (Mob m : out) TamerPartner.bond( m ).attackOrder( ch );
			if (ch.sprite != null) TamerPartner.burst( ch.sprite, 0xFF6040, 6 );
			GLog.i( Messages.get( ContractSeal.class, "said_attack", ch.name() ) );

		} else {
			if (!Dungeon.level.passable[cell]
					|| !(Dungeon.level.heroFOV[cell] || Dungeon.level.visited[cell] || Dungeon.level.mapped[cell])){
				GLog.w( Messages.get( ContractSeal.class, "cant_go" ) );
				return;
			}
			//고른 칸과 그 둘레에 한 마리씩 자리를 나눠 줌 (가까운 소환수부터 가운데 자리)
			ArrayList<Integer> spots = spots( cell, out );
			ArrayList<Mob> left = new ArrayList<>( out );
			for (int spot : spots){
				if (left.isEmpty()) break;
				Mob best = null;
				for (Mob m : left){
					if (Char.hasProp( m, Char.Property.LARGE ) && !Dungeon.level.openSpace[spot]) continue;
					if (best == null || Dungeon.level.distance( m.pos, spot ) < Dungeon.level.distance( best.pos, spot )) best = m;
				}
				if (best == null) continue;
				TamerPartner.bond( best ).postOrder( spot );
				left.remove( best );
			}
			for (Mob m : left) TamerPartner.bond( m ).postOrder( cell );
			CellEmitter.get( cell ).burst( Speck.factory( Speck.LIGHT ), 4 );
			GLog.i( Messages.get( ContractSeal.class, "said_move" ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 0.7f, 1.4f );
	}

	private static ArrayList<Integer> spots( int cell, ArrayList<Mob> out ){
		PathFinder.buildDistanceMap( cell, Dungeon.level.passable, 3 );
		ArrayList<Integer> spots = new ArrayList<>();
		for (int d = 0; d <= 3; d++){
			for (int c = 0; c < Dungeon.level.length(); c++){
				if (PathFinder.distance[c] != d || Dungeon.level.avoid[c]) continue;
				Char on = Dungeon.level.heroFOV[c] ? Actor.findChar( c ) : null;
				if (on == null || out.contains( on )) spots.add( c );
			}
		}
		return spots;
	}

	//시작할 때·예전 저장을 불러올 때: 없으면 주고, 처음 한 번은 빈 유물 칸(없으면 빈 만능 칸)에 끼워 둠
	//(가방을 잃은 동안에도 잡히도록 칸과 가방을 직접 훑음)
	public static void grant( Hero hero ){
		if (hero.belongings.artifact instanceof ContractSeal || hero.belongings.misc instanceof ContractSeal) return;
		ContractSeal seal = null;
		for (Item it : hero.belongings.backpack) if (it instanceof ContractSeal) seal = (ContractSeal) it;
		boolean isNew = seal == null;
		if (isNew) seal = new ContractSeal();

		if (!seal.slotted && (hero.belongings.artifact == null || hero.belongings.misc == null)){
			//detach는 퀵슬롯에서도 빼므로 자리를 기억했다가 되돌림
			int slot = Dungeon.quickslot.getSlot( seal );
			if (!isNew) seal.detach( hero.belongings.backpack );
			if (hero.belongings.artifact == null) hero.belongings.artifact = seal;
			else                                  hero.belongings.misc = seal;
			seal.activate( hero );
			if (slot != -1) Dungeon.quickslot.setSlot( slot, seal );
		} else if (isNew && !seal.collect( hero.belongings.backpack )){
			//가방이 꽉 차 있어도 들어감 (버릴 수 없는 전용 유물)
			hero.belongings.backpack.items.add( seal );
		}
		seal.slotted = true;

		if (isNew && Dungeon.quickslot.getSlot( seal ) == -1){
			for (int s = 0; s < com.shatteredpixel.shatteredpixeldungeon.QuickSlot.SIZE; s++){
				if (Dungeon.quickslot.getItem( s ) == null){
					Dungeon.quickslot.setSlot( s, seal );
					break;
				}
			}
		}
	}
}
