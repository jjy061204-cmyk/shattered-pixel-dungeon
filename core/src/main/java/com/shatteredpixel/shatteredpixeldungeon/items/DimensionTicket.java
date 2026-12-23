/*
 * Shattered Pixel Dungeon 모드
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.ModernLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.InterlevelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

//차원 이동 카드 (12-14 개편): 충전 2칸짜리 하나뿐인 카드. 10층 텐구를 쓰러뜨리면 균열 앞에서 얻음(가득 찬 채로).
// - 던전에서 쓰면 충전 1칸을 써서 현대 세계로 가고, 떠난 자리를 카드에 기억함
// - 현대 세계에서 다시 쓰면 충전 없이 기억한 자리로 돌아감
// - 충전은 저절로 차지 않고, 보스를 쓰러뜨릴 때마다 1칸씩 참 (GameScene.bossSlain)
// - 현대 세계에 갇히지 않게 버리거나 던지거나 팔 수 없음. 가게에서도 팔지 않음
public class DimensionTicket extends Item {

	public static final String AC_USE = "USE";
	public static final int MAX_CHARGE = 2;

	{
		image = ItemSpriteSheet.DIMENSION_TICKET;
		defaultAction = AC_USE;
		stackable = false;
		unique = true;
	}

	private int charge = MAX_CHARGE;
	private int returnDepth = -1;
	private int returnBranch = 0;
	private int returnPos = -1;

	public int charge(){ return charge; }

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_USE );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );

		if (!action.equals( AC_USE )) return;

		if (Dungeon.level instanceof ModernLevel) {
			//현대 세계 → 떠났던 자리로 (충전을 쓰지 않음)
			goBack();
			return;
		}

		//본 던전에서만, 그리고 층간 이동이 막히지 않은 곳(보스전 중, 아뮬렛 소지 등 제외)에서만 사용 가능
		if (Dungeon.branch != 0 || !Dungeon.interfloorTeleportAllowed()) {
			GLog.w( Messages.get(this, "cant_use") );
			return;
		}
		if (charge <= 0) {
			GLog.w( Messages.get(this, "no_charge") );
			return;
		}

		charge--;
		returnDepth = Dungeon.depth;
		returnBranch = Dungeon.branch;
		returnPos = hero.pos;
		updateQuickslot();
		Catalog.countUse( getClass() );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );

		Level.beforeTransition();
		Invisibility.dispel();
		InterlevelScene.mode = InterlevelScene.Mode.RETURN;
		InterlevelScene.returnDepth = Dungeon.depth;
		InterlevelScene.returnBranch = ModernLevel.BRANCH;
		InterlevelScene.returnPos = -1;
		Game.switchScene( InterlevelScene.class );
	}

	private void goBack(){
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		Level.beforeTransition();
		Invisibility.dispel();
		InterlevelScene.mode = InterlevelScene.Mode.RETURN;
		if (returnDepth > 0) {
			InterlevelScene.returnDepth = returnDepth;
			InterlevelScene.returnBranch = returnBranch;
			InterlevelScene.returnPos = returnPos;
		} else {
			//기록이 없으면(예전 저장) 지금 층 번호의 본 던전 입구로
			InterlevelScene.returnDepth = Dungeon.depth;
			InterlevelScene.returnBranch = 0;
			InterlevelScene.returnPos = -1;
		}
		returnDepth = -1; returnBranch = 0; returnPos = -1;
		Game.switchScene( InterlevelScene.class );
	}

	//보스를 쓰러뜨리면 지닌 카드가 1칸 참
	public static void onBossSlain(){
		if (Dungeon.hero == null) return;
		DimensionTicket card = Dungeon.hero.belongings.getItem( DimensionTicket.class );
		if (card == null || card.charge >= MAX_CHARGE) return;
		card.charge++;
		updateQuickslot();
		GLog.p( Messages.get( DimensionTicket.class, "recharged", card.charge, MAX_CHARGE ) );
	}

	@Override
	public String status() {
		return charge + "/" + MAX_CHARGE;
	}

	@Override
	public String desc() {
		String desc = super.desc() + "\n\n" + Messages.get(this, "charge", charge, MAX_CHARGE);
		if (Dungeon.level instanceof ModernLevel && returnDepth > 0) {
			desc += "\n" + Messages.get(this, "dest", com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.floor( returnDepth ));
		}
		return desc;
	}

	private static final ItemSprite.Glowing BLUE = new ItemSprite.Glowing( 0x66CCFF );

	@Override
	public ItemSprite.Glowing glowing() {
		return BLUE;
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	//팔 수 없음 (현대 세계에 갇히지 않게)
	@Override
	public int value() {
		return 0;
	}

	private static final String CHARGE = "card_charge";
	private static final String DEPTH  = "return_depth";
	private static final String BRANCH = "return_branch";
	private static final String POS    = "return_pos";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CHARGE, charge );
		bundle.put( DEPTH, returnDepth );
		bundle.put( BRANCH, returnBranch );
		bundle.put( POS, returnPos );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		//예전 저장(여러 장 겹친 소모품 카드)은 가득 찬 카드 한 장으로
		charge = bundle.contains( CHARGE ) ? bundle.getInt( CHARGE ) : MAX_CHARGE;
		returnDepth = bundle.contains( DEPTH ) ? bundle.getInt( DEPTH ) : -1;
		returnBranch = bundle.contains( BRANCH ) ? bundle.getInt( BRANCH ) : 0;
		returnPos = bundle.contains( POS ) ? bundle.getInt( POS ) : -1;
		quantity( 1 );
	}
}
