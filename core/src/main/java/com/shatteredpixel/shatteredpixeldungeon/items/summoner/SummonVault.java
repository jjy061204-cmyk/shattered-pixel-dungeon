/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사의 전용 보관함 — 소환수를 담아 두는 곳 (테이머의 테이밍 캡슐 대신)
 *  - 담을 수 있는 수에 제한이 없음
 *  - 포획(쓰러진 기운에 던지기)은 없음: 소환수는 소환 주문서로만 얻음
 *  - 꺼내기·들이기·쉬기·기술·승급·강화(소환수 체력·공격력 +10%씩)는 테이밍 캡슐과 같은 틀 (TamingCapsule을 이어받음)
 */

package com.shatteredpixel.shatteredpixeldungeon.items.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

import java.util.ArrayList;

public class SummonVault extends TamingCapsule {

	{
		image = ItemSpriteSheet.SUMMON_VAULT;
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
		if (Dungeon.hero == null || Dungeon.hero.belongings == null) return null;
		return Dungeon.hero.belongings.getItem( SummonVault.class );
	}

	//예전 판(캡슐에 소환수가 들어 있던 소환사)에서 옮겨 담음
	public void takeFrom( TamingCapsule old ){
		stored.addAll( old.stored );
		old.stored.clear();
		adoptUid( old );
		level( old.level() );
	}
}
