/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 소환수 저장소 — 『이차원 소환서』(ContractRing) 속에 들어 있음 (가방에 따로 들고 다니지 않음, 예전 판의 '소환수 책' 아이템)
 *  - 담을 수 있는 수에 제한이 없음
 *  - 포획(쓰러진 기운에 던지기)은 없음: 소환수는 소환 주문서로만 얻음
 *  - 꺼내기·들이기·쉬기·기술·승급·강화(소환수 체력·공격력 +10%씩)는 테이밍 캡슐과 같은 틀 (TamingCapsule을 이어받음)
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

import java.util.ArrayList;

public class SummonVault extends TamingCapsule {

	{
		image = ItemSpriteSheet.SUMMON_TOME;
		defaultAction = AC_PARTNERS;
	}

	//담을 수 있는 수에 제한이 없음
	public static final int UNLIMITED = 9999;

	@Override
	public int slots(){
		return UNLIMITED;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_CAPTURE );
		return actions;
	}

	@Override
	public String defaultAction(){
		return AC_PARTNERS;
	}

	@Override
	public void execute( Hero hero, String action ){
		if (action.equals( AC_CAPTURE )) return;
		super.execute( hero, action );
	}

	@Override
	public String status(){
		return Integer.toString( count() );
	}

	@Override
	public String desc(){
		String d = Messages.get( this, "desc", Math.round( (powerBonus() - 1f) * 100 ), TamerPartner.maxOut() );
		ArrayList<Mob> ps = partners();
		if (!ps.isEmpty()){
			d += "\n\n" + Messages.get( TamingCapsule.class, "list_head" );
			for (Mob m : ps){
				TamerPartner.Bond b = m.buff( TamerPartner.Bond.class );
				d += "\n- " + Messages.get( this, "list_line", b == null ? 1 : b.stars, m.name(), b == null ? 1 : b.level, m.HP, m.HT );
			}
		}
		return d;
	}

	public static boolean is( TamingCapsule c ){
		return c instanceof SummonVault;
	}

	//지금 영웅의 보관함 (없으면 null)
	public static SummonVault get(){
		SummonTome r = SummonTome.held( Dungeon.hero );
		return r == null ? null : r.vault();
	}

	//예전 판(캡슐에 소환수가 들어 있던 소환사)에서 옮겨 담음
	public void takeFrom( TamingCapsule old ){
		stored.addAll( old.stored );
		old.stored.clear();
		adoptUid( old );
		level( old.level() );
	}

	//소환수는 소환서 안에서 빨리 회복함 (테이머의 캡슐보다 2.5배, 체력 35%면 다시 부를 수 있음 — 특성으로 더 낮아짐)
	@Override
	protected float restThreshold(){
		return summonThreshold() - 0.15f;
	}

	//매 턴 소환서 속 휴식(체력·고유기 대기)과 소환서 전용기·궁극기 대기를 돌리는 버프
	//(테이머는 '쓰러진 기운' Remnants가 돌리지만 소환사는 그 버프가 없음 — 12-24까지 회복이 아예 멈춰 있던 버그)
	public static class VaultRest extends Buff {
		{
			revivePersists = true;
		}
		@Override
		public boolean act(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap instanceof SummonVault) cap.restTick();
			spend( TICK );
			return true;
		}
	}

	@Override
	public void restTick(){
		int p = com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero == null ? 0
				: com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero.pointsInTalent( com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent.QUICK_REST );
		float rate = 1f + 0.25f * p;
		SummonTome tome = SummonTome.held( com.shatteredpixel.shatteredpixeldungeon.Dungeon.hero );
		if (tome != null) tome.tick();
		for (com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob m : stored){
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.Bond b = m.buff( com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner.Bond.class );
			if (b != null && b.activeCd > 0) b.activeCd--;
			if (m.HP < m.HT) m.HP = Math.min( m.HT, m.HP + Math.max( 1, Math.round( m.HT / 24f * rate ) ) );
		}
	}
}
